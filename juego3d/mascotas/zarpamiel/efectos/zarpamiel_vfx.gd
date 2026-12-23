extends "res://juego3d/mascotas/cromante/efectos/cromante_vfx.gd"
## Los golpes de Zarpamiel: lo que se ve. Usa las mismas piezas que los hechizos de Cromante (estallidos que nacen en el mundo y se animan solos) y suma lo suyo:
## garras que pasan, la marca que dejan, la estela por donde pasó la mano de verdad, tierra, y miel.
## Sin daño, sin empujes y sin reglas de combate: en el instante de cada golpe le avisa a él (avisa) y el juego decide.
##
##     fx.efecto(&"zarpa_der")      # los nombres están en eventos.gd; los pide zarpamiel.gd a tiempo con cada animación
const S_GARRA := preload("garra.gdshader")
const S_ESTELA := preload("estela.gdshader")
const S_MIEL := preload("miel.gdshader")
const S_SUELO_Z := preload("suelo_zarpa.gdshader")
const S_BRAMA := preload("brama.gdshader")
const S_BURBUJA := preload("burbuja.gdshader")
const S_PIEDRA := preload("../../bastionte/efectos/piedra_fx.gdshader")
const S_ONDA := preload("../../bastionte/efectos/onda.gdshader")
const MIS_DIBUJOS := preload("dibujitos.png")
const MIS_FORMAS := preload("formas.glb")
# los dibujitos que cambian
const TAJO := 6
const TERRON := 10
const PASTO := 13
const VENA := 14
const MECHON := 15

const AMBAR := Color(1.0, 0.62, 0.12)
const MIEL := Color(1.0, 0.45, 0.05)
const CREMA := Color(1.0, 0.93, 0.72)
const POLVO := Color(1.0, 0.94, 0.83)
const BARRO: Array[Color] = [Color(0.56, 0.36, 0.20), Color(0.64, 0.42, 0.24), Color(0.46, 0.28, 0.15), Color(0.72, 0.50, 0.30)]
const HOJAS: Array[Color] = [Color(0.42, 0.74, 0.44), Color(0.34, 0.64, 0.40), Color(0.60, 0.84, 0.50)]
const DORADOS: Array[Color] = [Color(1.0, 0.62, 0.12), Color(1.0, 0.80, 0.30), Color(1.0, 0.45, 0.06), Color(1.0, 0.93, 0.66)]
const CHARCO: Array[Color] = [Color(1.0, 0.77, 0.20), Color(1.0, 0.84, 0.32), Color(1.0, 0.70, 0.13), Color(1.0, 0.80, 0.26), Color(1.0, 0.77, 0.20), Color(1.0, 0.73, 0.16)]
const PELOS: Array[Color] = [Color(0.92, 0.90, 0.86), Color(0.78, 0.76, 0.74), Color(0.20, 0.17, 0.20), Color(0.28, 0.24, 0.27)]


func _ready() -> void:
	super()
	dibujos = MIS_DIBUJOS


# ------------------------------------------------------------------ dónde está cada cosa
func _boca() -> Vector3: return mago.hueso("Cabeza", Vector3(0, -0.02, 0.44))
func _cabeza(mas := Vector3(0, 0.30, 0.10)) -> Vector3: return mago.hueso("Cabeza", mas)
func _nariz() -> Vector3: return mago.hueso("Nariz", Vector3(0, 0, 0.02))
func _calor() -> float: return 1.0 if mago.clip() == &"furia" else clampf(0.18 + 0.82 * mago.furia, 0.0, 1.0)
func _blanco(alto := 0.62) -> Vector3: return mago.punto(mago.enemigo, alto)


## El lomo, de la punta de la cola a la frente: por ahí corre la miel.
func _lomo() -> Array[Vector3]:
	var es := _e()
	var l: Array[Vector3] = [mago.hueso("Cola_5", Vector3(0, 0.10, 0)), mago.hueso("Cola_3", Vector3(0, 0.05, 0)), mago.hueso("Cola_1", Vector3(0, 0.07, 0))]
	for q in [["Cadera", 0.21], ["Cuerpo", 0.21], ["Pecho", 0.20], ["Cuello", 0.20], ["Cabeza", 0.30], ["Copete", 0.03]]: l.append(mago.hueso(q[0], Vector3(0, q[1], 0)))
	return l if es > 0.0 else l


func _hasta(l: Array[Vector3], u: float) -> Array[Vector3]:
	var r: Array[Vector3] = []
	for i in 9: r.append(_en(l, u * i / 8.0))
	return r


func _en(l: Array[Vector3], u: float) -> Vector3:
	var x := clampf(u, 0.0, 1.0) * (l.size() - 1)
	var i := mini(int(x), l.size() - 2)
	return l[i].lerp(l[i + 1], x - i)


# ------------------------------------------------------------------ ZARPAZOS: derecha, izquierda y las dos en cruz
func _aranazo_der() -> void: _aranazo(1.0)
func _aranazo_izq() -> void: _aranazo(-1.0)
func _zarpa_der() -> void: _zarpa(1.0, 0)
func _zarpa_izq() -> void: _zarpa(-1.0, 1)


## El ataque básico: tres rayas cortas y a otra cosa.
func _aranazo(l: float) -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var a := _blanco(0.58)
	_tajo(b, l, 0.44, 0.76, 0.36, 0.60, 0.0, 0.22)
	_estelas(b, ["Garras_R" if l > 0.0 else "Garras_L"], 0.0, 0.10, 0.045 * es)
	_marca(b, a, l * 0.52, 0.72, 0.045, 0.38)
	_golpazo(b, a, 0.05, 0.58, (-_lado() * l + Vector3.DOWN * 0.40 + _frente() * 0.35).normalized())
	_llega(b, 0.05, &"aranazo", a, 0, &"aranazo_1" if l > 0.0 else &"aranazo_2", 0.62)
	_fin(b)


func _zarpa(l: float, parte: int) -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var a := _blanco(0.62)
	_tajo(b, l, 0.52, 0.86, 0.50, 0.80, 0.0, 0.30)
	_estelas(b, ["Garras_R" if l > 0.0 else "Garras_L"], 0.0, 0.12, 0.05 * es)
	_marca(b, a, l * 0.62, 0.95, 0.045, 0.46)
	_golpazo(b, a, 0.05, 0.85, (-_lado() * l + Vector3.DOWN * 0.45 + _frente() * 0.35).normalized())
	_llega(b, 0.05, &"zarpazos", a, parte, &"tajo_%d" % (parte + 1), 0.85)
	_fin(b)


func _zarpa_cruz() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var a := _blanco(0.66)
	var pi := _piso(a)
	for l in [1.0, -1.0]:
		_tajo(b, l, 1.02, 0.94, 0.62, 0.78, 0.0 if l > 0.0 else 0.015, 0.36)
		_marca(b, a, l * 0.80, 1.45, 0.045, 0.50)
	_estelas(b, ["Garras_R", "Garras_L"], 0.0, 0.12, 0.06 * es)
	_golpazo(b, a, 0.05, 1.45, (Vector3.DOWN + _frente() * 0.8).normalized())
	_onda(b, 0, pi, 0.06, 0.42, Vector2(0.2, 1.30), Vector2(0.40, 0.08), Color(1.0, 0.84, 0.56), Color(1.0, 0.98, 0.90))
	_polvo(b, pi, 10, 0.07, 1.0)
	_llega(b, 0.05, &"zarpazos", a, 2, &"tajo_cruz", 1.0)
	_fin(b)


# ------------------------------------------------------------------ SALTO ZARPA: se le tira encima, se le cuelga, lo muele, y se va con una voltereta
func _estela() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var de: Vector3 = mago.global_position + Vector3.UP * 0.35 * es
	var a := _blanco(0.95)
	var d := (a - de) * Vector3(1, 0, 1)
	a -= d.normalized() * minf(0.62 * es, d.length())
	var ca: Array[Vector3] = []
	for i in 9: ca.append(de.lerp(a, i / 8.0) + Vector3.UP * 0.34 * es * sin(PI * i / 8.0))
	_estelas(b, ["Garras_R", "Garras_L"], 0.0, 0.33, 0.05 * es, 0.20)
	_part(b, CHISPA, 20, 0.26, 0.02, {"lista": ca, "orden": 1.0, "retardo": 0.30, "riega": 0.24 * es, "dir": d, "abre": 0.03, "vel": Vector2(0.4, 1.2), "tam": Vector2(0.10, 0.20) * es, "larga": 3.6, "color": Color(1.0, 0.98, 0.92, 0.75), "tapa": 0.6, "arrastre": 1.0})
	_part(b, SUAVE, 20, 0.40, 0.03, {"lista": ca, "orden": 1.0, "retardo": 0.30, "riega": 0.14 * es, "vel": Vector2(0.0, 0.3), "tam": Vector2(0.06, 0.12) * es, "colores": DORADOS, "tapa": 0.2})
	_part(b, MECHON, 5, 0.55, 0.04, {"lista": ca, "orden": 1.0, "retardo": 0.30, "riega": 0.12 * es, "vel": Vector2(0.1, 0.4), "tam": Vector2(0.06, 0.10) * es, "colores": PELOS, "gira": 1.0, "gravedad": 1.2, "ladeo": 0.12, "tapa": 1.0})
	_fin(b)


func _muele() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var quien := _a_quien()
	var lugar := [_blanco(0.80)]
	var ha := func() -> Vector3:
		if mago._vale(quien[0]): lugar[0] = mago.punto(quien[0], 0.80)
		return lugar[0]
	_estelas(b, ["Garras_R", "Garras_L"], 0.0, 0.72, 0.055 * es, 0.13)
	# la nube de pelea: humito, estrellas y tajos que saltan para todos lados
	_sigue(b, _part(b, HUMO, 16, 0.42, 0.0, {"aro": 0.32, "alto": 0.8, "vel": Vector2(0.4, 1.3), "sube": Vector2(-0.2, 0.8), "tam": Vector2(0.24, 0.42), "crece": Vector2(0.45, 1.3), "color": Color(POLVO, 0.80), "sortea": 2.0, "gira": 0.4, "retardo": 0.52, "aparece": Vector2(0.12, 0.35), "tapa": 0.95, "capa": 5}), ha)
	_sigue(b, _part(b, ESTRELLA, 9, 0.60, 0.05, {"aro": 0.20, "vel": Vector2(0.9, 2.3), "sube": Vector2(0.8, 2.6), "tam": Vector2(0.09, 0.16), "colores": DORADOS, "gira": 1.2, "gravedad": 4.0, "retardo": 0.50, "tapa": 1.0}), ha)
	for i in 5:
		var t := 0.06 + 0.12 * i
		var l := 1.0 if i % 2 == 0 else -1.0
		var co := (_lado() * l * _azar.randf_range(0.02, 0.18) + Vector3.UP * _azar.randf_range(-0.22, 0.26))
		var en := func() -> Vector3: return ha.call() + co
		_marca(b, en, l * _azar.randf_range(0.45, 1.05), _azar.randf_range(0.80, 1.05), t - 0.01, 0.27)
		_sigue(b, _part(b, CHISPA, 8, 0.34, t, {"aro": 0.05, "vel": Vector2(1.6, 4.4), "sube": Vector2(-1.0, 3.4), "tam": Vector2(0.06, 0.12), "larga": 2.8, "colores": DORADOS, "gravedad": 7.0, "arrastre": 2.0, "tapa": 0.2}), en)
		_sigue(b, _part(b, DESTELLO, 1, 0.15, t, {"tam": Vector2(0.95, 0.95), "crece": Vector2(0.6, 1.1), "color": CREMA, "aparece": Vector2(0.05, 0.2), "tapa": 0.2}), en)
		if i % 2 == 0: _miel(b, lugar[0] + co, 3, t, Vector2(0.8, 2.2), Vector2(0.8, 2.6), Vector2(0.030, 0.055), 0.9)
		b.avisos.append([t, func() -> void:
			var p: Vector3 = en.call()
			mago.suena(&"tajo_%d" % (1 + i % 3), 0.65, p)
			mago.avisa(&"salto_zarpa", p, quien[0], i), false])
	_fin(b)


func _patada() -> void:
	var b := _nace()
	var es := _e()
	var f := _frente()
	var a := _blanco(0.70)
	var p: Vector3 = a - f * 0.24
	_part(b, DESTELLO, 1, 0.24, 0.0, {"en": p, "tam": Vector2(1.7, 1.7), "crece": Vector2(0.5, 1.1), "color": CREMA, "aparece": Vector2(0.04, 0.2), "tapa": 0.2})
	_part(b, ARO, 1, 0.30, 0.0, {"en": p, "tam": Vector2(1.6, 1.6), "crece": Vector2(0.15, 1.0), "color": AMBAR, "aparece": Vector2(0.02, 0.2), "tapa": 0.5})
	_part(b, ESTRELLA, 7, 0.75, 0.0, {"en": p, "dir": f + Vector3.UP * 0.5, "abre": 0.8, "vel": Vector2(1.4, 3.6), "tam": Vector2(0.10, 0.17), "colores": DORADOS, "gira": 1.2, "gravedad": 5.0, "tapa": 1.0})
	_part(b, CHISPA, 14, 0.40, 0.0, {"en": p, "dir": f, "abre": 0.75, "vel": Vector2(2.0, 5.4), "tam": Vector2(0.07, 0.13), "larga": 3.0, "colores": DORADOS, "gravedad": 5.0, "arrastre": 2.0, "tapa": 0.2})
	_part(b, HUMO, 9, 0.50, 0.0, {"en": p, "aro": 0.12, "vel": Vector2(1.0, 2.4), "sube": Vector2(-0.4, 1.0), "tam": Vector2(0.24, 0.40), "crece": Vector2(0.4, 1.4), "color": Color(POLVO, 0.75), "sortea": 2.0, "tapa": 0.95})
	_estelas(b, ["GarrasPie_R", "GarrasPie_L"], 0.02, 0.30, 0.05 * es, 0.16)
	_luz(b, 0.30, 0.0, p, AMBAR, 2.4, 3.6)
	_llega(b, 0.0, &"salto_zarpa", a, 9, &"", 0.0)
	_fin(b)


# ------------------------------------------------------------------ MOLINETE: gira con las garras afuera y les pega a todos los de alrededor
func _molinete() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var dura := 0.86
	var gira := func() -> float:                              # hacia dónde está mirando su cuerpo de verdad: así las garras salen de sus manos
		var z: Vector3 = (mago.esqueleto.global_transform.basis * mago.esqueleto.get_bone_global_pose(mago._h["Cuerpo"]).basis).z
		return atan2(z.x, z.z)
	for i in 2:
		var m := _mat(S_GARRA, {"modo": 2, "vida": dura, "ruido": T_RUIDO, "semilla": float(i) * 3.0, "calor": _calor(), "cuantas": 4.0 if i == 0 else 3.0})
		var n := _malla(b, _falda(), m, dura, 0.0, Vector3.ZERO, 8 + i)
		b.hace.append([0.0, dura, func(t: float) -> void:
			var k := smoothstep(0.0, 0.16, t) * (1.0 - smoothstep(dura - 0.16, dura, t))
			var g: float = ([1.0, 0.80][i] as float) * (0.60 + 0.40 * k)
			n.global_transform = Transform3D((Basis(Vector3.RIGHT, 0.12 * sin(t * 9.0 + i)) * Basis(Vector3.BACK, 0.12 * cos(t * 9.0 + i))).scaled(Vector3(g, [1.0, -0.8][i], g) * es), mago.global_position + Vector3.UP * ([0.66, 0.34][i] as float) * es)
			m.set_shader_parameter("fase", (gira.call() as float) + PI * 0.5 + 0.30 * i)
			m.set_shader_parameter("fuerza", k * ([1.0, 0.80][i] as float))])
	_estelas(b, ["Garras_R", "Garras_L"], 0.0, dura - 0.06, 0.05 * es, 0.12)
	var pi := _piso(mago.global_position)
	_zuelo(b, 1, 1.35 * es, 2.6, 0.04, pi, {"tarda": 0.75, "giro": _azar.randf() * TAU})
	# el viento: polvo y pasto que salen en espiral
	var pie := func() -> Vector3: return _piso(mago.global_position) + Vector3.UP * 0.06
	for i in 3:
		_sigue(b, _part(b, HUMO, 9, 0.55, 0.05 + 0.24 * i, {"aro": 0.62 * es, "vel": Vector2(0.9, 2.0), "sube": Vector2(0.2, 0.9), "tam": Vector2(0.20, 0.36) * es, "crece": Vector2(0.5, 1.5), "color": Color(POLVO, 0.62), "sortea": 2.0, "remolino": 0.42, "gira": 0.4, "retardo": 0.20, "tapa": 0.95}), pie, true)
	_sigue(b, _part(b, PASTO, 26, 0.80, 0.04, {"aro": 0.50 * es, "vel": Vector2(0.9, 2.2), "sube": Vector2(1.0, 3.0), "tam": Vector2(0.09, 0.16) * es, "colores": HOJAS, "remolino": 0.55, "gira": 1.4, "gravedad": 4.2, "retardo": 0.62, "arrastre": 1.6, "tapa": 1.0}), pie, true)
	_sigue(b, _part(b, CHISPA, 22, 0.36, 0.04, {"aro": 0.85 * es, "alto": 0.4 * es, "vel": Vector2(1.2, 3.2), "sube": Vector2(0.0, 1.0), "tam": Vector2(0.07, 0.13) * es, "larga": 3.0, "colores": DORADOS, "remolino": 0.25, "retardo": 0.62, "tapa": 0.2}), func() -> Vector3: return mago.global_position + Vector3.UP * 0.58 * es)
	var quien := _a_quien()
	for i in 3:
		var t: float = [0.12, 0.42, 0.74][i]
		_onda(b, 0, _piso(mago.global_position), t, 0.42, Vector2(0.75, 1.65) * es, Vector2(0.34, 0.08) * es, Color(0.98, 0.86, 0.64), Color(1.0, 0.98, 0.90))
		if mago._vale(quien[0]):
			_golpazo(b, _blanco(0.55), t, 0.70, (_blanco(0.55) - mago.global_position).normalized())
			_marca(b, _blanco(0.55), _azar.randf_range(-0.30, 0.30), 0.95, t - 0.01, 0.30)
		b.avisos.append([t, func() -> void:
			mago.suena(&"tajo_%d" % (i + 1), 0.75)
			mago.avisa(&"molinete", mago.global_position, quien[0], i), false])
	_fin(b)


func _frena() -> void:                                         # frena resbalando, y a Bufanda le quedan dando vueltas las estrellas
	var b := _nace()
	var es := _e()
	var p := _piso(mago.global_position)
	_part(b, HUMO, 14, 0.60, 0.0, {"en": p + Vector3.UP * 0.06, "aro": 0.38 * es, "vel": Vector2(1.0, 2.2) * es, "sube": Vector2(0.1, 0.7), "tam": Vector2(0.22, 0.38) * es, "crece": Vector2(0.5, 1.4), "color": Color(POLVO, 0.80), "sortea": 2.0, "remolino": 0.12, "tapa": 0.95})
	_terrones(b, p + Vector3.UP * 0.05, 7, 0.0, Vector2(1.0, 2.4), Vector2(1.0, 2.4), Vector2(0.05, 0.10), 0.9)
	var g := func() -> Vector3: return mago.hueso("Cobra_Cabeza", Vector3(0, 0.12, 0))
	for i in 4:
		var n := _part(b, ESTRELLA, 1, 0.95, 0.06, {"tam": Vector2(0.10, 0.10) * es, "color": Color(1.0, 0.86, 0.30), "aparece": Vector2(0.12, 0.8), "tapa": 1.0})
		b.hace.append([0.06, 1.01, func(t: float) -> void: n.global_position = g.call() + Vector3(sin(t * 8.0 + i * TAU / 4.0) * 0.17, 0.025 * sin(t * 11.0 + i), cos(t * 8.0 + i * TAU / 4.0) * 0.17) * es])
	_fin(b)


# ------------------------------------------------------------------ EXCAVADA: cava, se zambulle, y sale por abajo del enemigo
func _cava() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var f := _frente()
	var p := _piso(mago.global_position + f * 0.42 * es)
	_zuelo(b, 0, 0.78 * es, 2.8, 0.0, p, {"tarda": 0.42, "giro": _azar.randf() * TAU})
	for i in 4:                                               # la tierra le sale por atrás, por entre las patas
		var l := 1.0 if i % 2 == 0 else -1.0
		var di := (-f + _lado() * l * 0.55 + Vector3.UP * 1.15).normalized()
		var q := p + _lado() * l * 0.16 * es + Vector3.UP * 0.08
		var t := 0.02 + 0.085 * i
		_terrones(b, q, 7, t, Vector2(2.0, 4.6), Vector2.ZERO, Vector2(0.05, 0.13), 1.1, di, 0.30)
		_part(b, HUMO, 6, 0.55, t, {"en": q, "dir": di, "abre": 0.4, "vel": Vector2(1.0, 2.8), "tam": Vector2(0.20, 0.34) * es, "crece": Vector2(0.4, 1.5), "color": Color(0.90, 0.72, 0.52, 0.80), "sortea": 2.0, "tapa": 0.95})
		_part(b, PASTO, 6, 0.75, t, {"en": q, "dir": di, "abre": 0.5, "vel": Vector2(1.8, 3.8), "tam": Vector2(0.08, 0.15) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 6.0, "arrastre": 1.0, "tapa": 1.0})
	_fin(b)


func _zambulle() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var p := _piso(mago.global_position + _frente() * 0.42 * es)
	_terrones(b, p + Vector3.UP * 0.05, 14, 0.0, Vector2(0.6, 1.8), Vector2(1.8, 4.0), Vector2(0.06, 0.14), 1.1)
	_part(b, HUMO, 12, 0.65, 0.0, {"en": p + Vector3.UP * 0.05, "aro": 0.26 * es, "vel": Vector2(0.8, 2.0), "sube": Vector2(0.4, 1.8), "tam": Vector2(0.24, 0.40) * es, "crece": Vector2(0.5, 1.5), "color": Color(0.90, 0.72, 0.52, 0.85), "sortea": 2.0, "tapa": 0.95})
	_onda(b, 0, p, 0.0, 0.44, Vector2(0.3, 1.10) * es, Vector2(0.40, 0.08) * es, Color(0.94, 0.78, 0.56), Color(1.0, 0.96, 0.86))
	_fin(b)


## Va por abajo: la tierra se levanta donde va pasando y se vuelve a hundir.
func _tunel() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var dura := 0.66
	var ma := _mat(S_PIEDRA, {"modo": 2})
	var aca := _piso(mago.global_position)
	for j in 3:
		var n := _n(16)
		var tr: Array[Transform3D] = []
		var cu: Array[Color] = []
		var co: Array[Color] = []
		for i in n:
			tr.append(Transform3D(Basis.IDENTITY.scaled(Vector3.ZERO), Vector3.ZERO))
			cu.append(Color((i + j / 3.0) / n * dura, _azar.randf_range(0.42, 0.62), 0.30, _azar.randf()))
			co.append(HOJAS[_azar.randi() % 3].darkened(0.12) if _azar.randf() < 0.22 else BARRO[_azar.randi() % 4].lightened(0.10))
		var g := _muchas(b, _mia("Terron_%d" % (j + 1)), tr, cu, co, ma, 1.6, 0.0, 1)
		g.position = aca
		var hecho := [0]
		var ra := RandomNumberGenerator.new()
		ra.seed = _azar.randi()
		b.hace.append([0.0, dura + 0.05, func(t: float) -> void:
			while hecho[0] < n and cu[hecho[0]].r <= t:
				var i: int = hecho[0]
				var p := _piso(mago.global_position + _lado() * ra.randf_range(-0.24, 0.24) * es + _frente() * ra.randf_range(-0.06, 0.16) * es)
				g.multimesh.set_instance_transform(i, Transform3D(Basis.from_euler(Vector3(ra.randf(), ra.randf(), ra.randf()) * TAU).scaled(Vector3.ONE * ra.randf_range(0.14, 0.27) * es), p + Vector3.UP * 0.03 - aca))
				hecho[0] += 1])
	var lo := _malla(b, _mia("Monticulo"), _mat(S_PIEDRA, {"modo": 3, "tinte": BARRO[1]}), dura + 0.12, 0.0, Vector3.ZERO, 1)
	b.hace.append([0.0, dura + 0.12, func(t: float) -> void:
		var k := smoothstep(0.0, 0.10, t) * (1.0 - smoothstep(dura - 0.04, dura + 0.12, t))
		lo.global_transform = Transform3D(Basis(Vector3.UP, mago.rotation.y + 0.5 * sin(t * 31.0)).scaled(Vector3(1.0 + 0.10 * sin(t * 47.0), k * (1.05 + 0.18 * sin(t * 39.0)), 1.0) * es * 0.95), _piso(mago.global_position))])
	var pie := func() -> Vector3: return _piso(mago.global_position) + Vector3.UP * 0.12
	for i in 5:
		_sigue(b, _part(b, HUMO, 4, 0.45, 0.04 + 0.12 * i, {"ancho": 0.4 * es, "hondo": 0.4 * es, "dir": Vector3.UP - _frente() * 0.6, "abre": 0.5, "vel": Vector2(0.4, 1.4), "tam": Vector2(0.16, 0.28) * es, "crece": Vector2(0.5, 1.4), "color": Color(0.92, 0.76, 0.56, 0.72), "sortea": 2.0, "tapa": 0.95}), pie)
		_sigue(b, _part(b, PASTO, 3, 0.55, 0.04 + 0.12 * i, {"ancho": 0.4 * es, "hondo": 0.3 * es, "dir": Vector3.UP, "abre": 0.5, "vel": Vector2(1.0, 2.2), "tam": Vector2(0.08, 0.13) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 6.0, "tapa": 1.0}), pie)
	_fin(b)


func _erupcion() -> void:
	var b := _nace()
	var es := _e()
	var f := _frente()
	var p := _piso(mago.global_position)
	var a := _blanco(0.70)
	_zuelo(b, 0, 1.15 * es, 3.2, 0.0, p, {"tarda": 0.12, "giro": _azar.randf() * TAU})
	_terrones(b, p + Vector3.UP * 0.05, 34, 0.0, Vector2(0.4, 2.6), Vector2(2.6, 6.4), Vector2(0.07, 0.22), 1.35)
	_terrones(b, p + Vector3.UP * 0.05, 12, 0.03, Vector2(1.6, 3.4), Vector2(1.2, 3.0), Vector2(0.05, 0.12), 1.2)
	for i in 2: _part(b, HUMO, 13, 0.85 + 0.2 * i, 0.02 + 0.05 * i, {"en": p + Vector3.UP * 0.08, "aro": 0.22 * es, "vel": Vector2(0.3, 1.5 + i), "sube": Vector2(1.0, 4.4 - 2.4 * i), "tam": Vector2(0.34, 0.62) * es, "crece": Vector2(0.45, 1.5), "color": Color(0.90, 0.71, 0.50, 0.90), "sortea": 2.0, "gira": 0.3, "arrastre": 3.2, "tapa": 0.96, "capa": 5})
	_part(b, PASTO, 22, 1.0, 0.0, {"en": p, "aro": 0.35 * es, "vel": Vector2(0.6, 2.4), "sube": Vector2(2.2, 5.0), "tam": Vector2(0.09, 0.17) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 7.5, "arrastre": 0.9, "tapa": 1.0})
	_onda(b, 0, p, 0.0, 0.55, Vector2(0.25, 1.9) * es, Vector2(0.62, 0.12) * es, Color(0.94, 0.76, 0.52), Color(1.0, 0.96, 0.84))
	# el gancho, de abajo hacia arriba
	for i in 2:
		var m := _mat(S_GARRA, {"modo": 0, "vida": 0.42, "ruido": T_RUIDO, "semilla": _azar.randf() * 9.0, "calor": _calor()})
		var n := _malla(b, _arco(), m, 0.42, 0.05 + 0.05 * i, Vector3.ZERO, 8)
		var ba := Basis(Vector3.RIGHT, -0.35 + 0.10 * i) * Basis(Vector3.BACK, -PI * 0.5) * Basis.from_scale(Vector3(0.98, 0.52, 0.98) * (1.0 - 0.18 * i))
		_pegado(b, n, Transform3D(ba, Vector3(0.10 - 0.20 * i, 0.06, 0.02)), 0.05 + 0.05 * i, 0.42)
	_estelas(b, ["Garras_R"], 0.04, 0.36, 0.06 * es, 0.18)
	_marca(b, a, PI * 0.5 + 0.22, 1.45, 0.02, 0.60)
	_golpazo(b, a, 0.0, 1.30, (Vector3.UP + f * 0.3).normalized())
	_llega(b, 0.0, &"excavada", a, 0, &"tajo_cruz", 0.9)
	_fin(b)


# ------------------------------------------------------------------ PROVOCA y ENOJO
func _pecho() -> void:                                         # se golpea el pecho: ¡bum!
	var b := _nace()
	var es := _e()
	var p: Vector3 = mago.hueso("Pecho", Vector3(0, -0.10, 0.30))
	_part(b, ARO, 1, 0.34, 0.0, {"en": p, "tam": Vector2(1.10, 1.10) * es, "crece": Vector2(0.18, 1.0), "color": AMBAR, "aparece": Vector2(0.02, 0.2), "tapa": 0.6})
	_part(b, HUMO, 7, 0.42, 0.0, {"en": p, "aro": 0.10 * es, "dir": _frente() + Vector3.UP * 0.2, "abre": 0.9, "vel": Vector2(0.7, 1.7), "tam": Vector2(0.12, 0.20) * es, "crece": Vector2(0.4, 1.4), "color": Color(1.0, 0.95, 0.86, 0.75), "sortea": 2.0, "tapa": 0.95})
	_part(b, MECHON, 4, 0.60, 0.0, {"en": p, "dir": _frente() + Vector3.UP * 0.5, "abre": 0.7, "vel": Vector2(0.6, 1.5), "tam": Vector2(0.06, 0.09) * es, "colores": PELOS, "gira": 1.0, "gravedad": 2.0, "ladeo": 0.10, "tapa": 1.0})
	_corre_miel(b, 0.0, 0.40)
	_fin(b)


func _pisoton_R() -> void: _pisoton(1.0)
func _pisoton_L() -> void: _pisoton(-1.0)


func _pisoton(l: float) -> void:
	var b := _nace()
	var es := _e()
	var p: Vector3 = _piso(mago.hueso("Mano_R" if l > 0.0 else "Mano_L"))
	_part(b, HUMO, 8, 0.45, 0.0, {"en": p + Vector3.UP * 0.05, "aro": 0.12 * es, "vel": Vector2(0.9, 1.9) * es, "sube": Vector2(0.1, 0.5), "tam": Vector2(0.15, 0.26) * es, "crece": Vector2(0.5, 1.4), "color": Color(POLVO, 0.80), "sortea": 2.0, "tapa": 0.95})
	_suelo(b, 1, 0.75 * es, 0.32, 0.0, p, {"corre": Vector2(0.10, 0.68) * es, "tarda": 0.26, "ancho": 0.16, "color": AMBAR, "claro": CREMA, "fuerza": 0.8})
	_terrones(b, p + Vector3.UP * 0.03, 5, 0.0, Vector2(0.5, 1.3), Vector2(1.0, 2.2), Vector2(0.035, 0.07), 0.8)
	_fin(b)


func _bufido() -> void:                                        # vapor por la nariz
	var b := _nace()
	var es := _e()
	for s in [-1.0, 1.0]:
		_part(b, HUMO, 7, 0.60, 0.0, {"en": _nariz() + _lado() * s * 0.03 * es, "dir": _lado() * s * 0.70 + _frente() * 0.9 + Vector3.DOWN * 0.10, "abre": 0.18, "vel": Vector2(1.4, 3.0) * es, "tam": Vector2(0.12, 0.20) * es, "crece": Vector2(0.3, 1.8), "color": Color(1.0, 0.95, 0.88, 0.80), "sortea": 2.0, "arrastre": 4.5, "retardo": 0.12, "tapa": 0.95})
	_vena(b, 0.0)
	_fin(b)


## La vena de enojo, que late arriba de la ceja.
func _vena(b: Dictionary, delay: float) -> void:
	var es := _e()
	var n := _part(b, VENA, 1, 0.85, delay, {"tam": Vector2(0.24, 0.24) * es, "color": Color(1.0, 0.20, 0.12), "crece": Vector2(1.0, 1.0), "aparece": Vector2(0.08, 0.75), "tapa": 1.0})
	b.hace.append([delay, delay + 0.85, func(t: float) -> void:
		n.global_position = _cabeza(Vector3(0.23, 0.40, 0.22))
		n.multimesh.set_instance_transform(0, Transform3D(Basis.from_scale(Vector3.ONE * es * 0.22 * (1.0 + 0.24 * absf(sin(t * 9.0)))), Vector3.ZERO))])


# ------------------------------------------------------------------ FURIA: la miel hierve, brama, y desata todo
func _furia_carga() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var pi := _piso(mago.global_position)
	var c := func() -> Vector3: return mago.hueso("Cuerpo", Vector3(0, 0.18, 0.05))
	_zuelo(b, 2, 1.75 * es, 1.9, 0.0, pi, {"tarda": 0.62, "corre": Vector2(0.05, 1.05), "giro": _azar.randf() * TAU})
	# la miel del suelo y del aire se le junta en el lomo, girando
	_sigue(b, _part(b, GOTA, 30, 0.50, 0.0, {"aro": 0.95 * es, "alto": 0.5 * es, "sube": Vector2(0.4, 1.4), "tam": Vector2(0.06, 0.12) * es, "colores": DORADOS, "iman": 1.0, "remolino": 0.75, "retardo": 0.34, "larga": 1.4, "aparece": Vector2(0.15, 0.9), "tapa": 0.9}), c, true)
	_sigue(b, _part(b, SUAVE, 26, 0.45, 0.0, {"aro": 1.1 * es, "alto": 0.8 * es, "tam": Vector2(0.08, 0.16) * es, "colores": DORADOS, "iman": 1.0, "remolino": 0.6, "retardo": 0.40, "aparece": Vector2(0.2, 0.9), "tapa": 0.1}), c, true)
	_llamas_miel(b, pi, 0.62 * es, 16, 0.10, 1.10, Vector2(0.26, 0.66) * es)
	_part(b, SUAVE, 22, 0.9, 0.10, {"en": pi + Vector3.UP * 0.05, "aro": 0.6 * es, "dir": Vector3.UP, "abre": 0.15, "vel": Vector2(0.8, 2.2), "tam": Vector2(0.04, 0.08) * es, "colores": DORADOS, "retardo": 0.9, "ladeo": 0.15, "titila": 0.4, "arrastre": 0.5, "tapa": 0.0})
	_part(b, HUMO, 8, 0.9, 0.15, {"en": pi + Vector3.UP * 0.2, "aro": 0.35 * es, "dir": Vector3.UP, "abre": 0.2, "vel": Vector2(0.7, 1.5), "tam": Vector2(0.28, 0.46) * es, "crece": Vector2(0.5, 1.5), "color": Color(1.0, 0.86, 0.62, 0.34), "sortea": 2.0, "retardo": 0.6, "tapa": 0.6, "capa": 2})
	_corre_miel(b, 0.0, 0.45)
	_luz(b, 1.3, 0.05, pi + Vector3.UP * 0.9, AMBAR, 2.4, 4.2, 0.45)
	_fin(b)


func _brama() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var f := _frente()
	var pi := _piso(mago.global_position)
	var m := _mat(S_BRAMA, {"ruido": T_RUIDO, "vida": 0.60, "largo": 2.7, "abre": 1.15})
	var n := _malla(b, _cono(), m, 0.60, 0.0, Vector3.ZERO, 8)
	b.hace.append([0.0, 0.60, func(_t: float) -> void: n.global_transform = Transform3D(Basis.looking_at(-(f + Vector3.UP * 0.10), Vector3.UP).scaled(Vector3.ONE * es), _boca())])
	_part(b, DESTELLO, 1, 0.34, 0.0, {"en": _boca() + f * 0.1, "tam": Vector2(1.9, 1.9) * es, "crece": Vector2(0.4, 1.1), "color": CREMA, "aparece": Vector2(0.06, 0.25), "tapa": 0.2})
	for i in 2:
		_suelo(b, 1, 2.9 * es, 0.52, 0.02 + 0.16 * i, pi, {"corre": Vector2(0.35, 2.7 - 0.45 * i) * es, "tarda": 0.42, "ancho": 0.70, "color": [AMBAR, MIEL][i], "claro": CREMA, "fuerza": 0.8 - 0.25 * i})
	_onda(b, 0, pi, 0.0, 0.60, Vector2(0.4, 2.6) * es, Vector2(0.60, 0.14) * es, Color(0.86, 0.72, 0.50), Color(1.0, 0.95, 0.82))
	_part(b, HUMO, 18, 0.75, 0.0, {"en": pi + Vector3.UP * 0.08, "aro": 0.45 * es, "vel": Vector2(2.2, 4.6), "sube": Vector2(0.1, 0.8), "tam": Vector2(0.24, 0.44) * es, "crece": Vector2(0.5, 1.6), "color": Color(POLVO, 0.70), "sortea": 2.0, "arrastre": 3.4, "retardo": 0.12, "tapa": 0.95})
	_part(b, PASTO, 20, 0.85, 0.0, {"en": pi, "aro": 0.6 * es, "vel": Vector2(2.0, 4.8), "sube": Vector2(0.8, 2.6), "tam": Vector2(0.08, 0.15) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 5.0, "arrastre": 1.8, "retardo": 0.12, "tapa": 1.0})
	_part(b, CHISPA, 26, 0.45, 0.0, {"en": _boca(), "dir": f + Vector3.UP * 0.1, "abre": 0.48, "vel": Vector2(3.0, 8.0), "tam": Vector2(0.07, 0.14) * es, "larga": 3.4, "colores": DORADOS, "arrastre": 2.4, "retardo": 0.22, "tapa": 0.2})
	_miel(b, mago.hueso("Cuerpo", Vector3(0, 0.26, 0)), 14, 0.0, Vector2(0.8, 2.4), Vector2(1.8, 3.8), Vector2(0.030, 0.062) * es, 1.4)
	_luz(b, 0.55, 0.0, _boca() + f * 0.5, AMBAR, 4.4, 5.5)
	_fin(b)


## Diez zarpas en un segundo y tres décimas.
func _furia_zarpas() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var quien := _a_quien()
	var lugar := [_blanco(0.66)]
	var ha := func() -> Vector3:
		if mago._vale(quien[0]): lugar[0] = mago.punto(quien[0], 0.66)
		return lugar[0]
	_part(b, CHISPA, 16, 0.24, 0.0, {"en": mago.global_position + Vector3.UP * 0.5 * es, "ancho": 0.7 * es, "alto": 0.7 * es, "hondo": 0.7 * es, "dir": _frente(), "abre": 0.03, "vel": Vector2(3.0, 7.0), "tam": Vector2(0.12, 0.22) * es, "larga": 3.8, "color": Color(1.0, 0.92, 0.72, 0.8), "tapa": 0.4})
	_estelas(b, ["Garras_R", "Garras_L"], 0.0, 1.24, 0.06 * es, 0.13)
	for i in 10:
		var t := 0.02 + 0.128 * i
		var l := 1.0 if i % 2 == 0 else -1.0
		_tajo(b, l, [0.75, 0.30, 1.05, 0.55, 0.15][i % 5], 0.92, 0.52, 0.76 + 0.05 * (i % 3), t, 0.24, 1.0)
		var co := _lado() * _azar.randf_range(-0.16, 0.16) + Vector3.UP * _azar.randf_range(-0.22, 0.26)
		var en := func() -> Vector3: return ha.call() + co
		_marca(b, en, l * [0.85, 0.35, 1.15, 0.60, 0.20][i % 5], _azar.randf_range(0.95, 1.30), t + 0.03, 0.30, 3.0, 1.0)
		_sigue(b, _part(b, CHISPA, 9, 0.34, t + 0.04, {"aro": 0.05, "vel": Vector2(1.8, 5.0), "sube": Vector2(-1.2, 3.8), "tam": Vector2(0.07, 0.13), "larga": 2.8, "colores": DORADOS, "gravedad": 7.0, "arrastre": 2.0, "tapa": 0.2}), en)
		_sigue(b, _part(b, DESTELLO, 1, 0.14, t + 0.04, {"tam": Vector2(1.15, 1.15), "crece": Vector2(0.6, 1.1), "color": Color(1.0, 0.86, 0.52), "aparece": Vector2(0.05, 0.2), "tapa": 0.2}), en)
		if i % 2 == 0: _miel(b, lugar[0] + co, 4, t + 0.04, Vector2(0.9, 2.8), Vector2(1.0, 3.4), Vector2(0.034, 0.066), 1.1)
		b.avisos.append([t + 0.04, func() -> void:
			var p: Vector3 = en.call()
			mago.suena(&"tajo_%d" % (1 + i % 3), 0.70, p)
			mago.avisa(&"furia", p, quien[0], i), false])
	var lu := _luz(b, 1.40, 0.0, lugar[0], AMBAR, 2.6, 3.8, 0.5)
	if lu: b.hace.append([0.0, 1.40, func(_t: float) -> void: lu.global_position = ha.call() + Vector3.UP * 0.2])
	_fin(b)


## Y cae con las dos manos: una cruz de garras gigante, y la miel que le quedaba salta para todos lados.
func _furia_fin() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var f := _frente()
	var a := _blanco(0.62)
	var p: Vector3 = _piso(mago.global_position + f * 0.62 * es)
	for l in [1.0, -1.0]:
		_marca(b, a + Vector3.UP * 0.32, l * 0.72, 2.7, 0.0 if l > 0.0 else 0.03, 0.52, 3.0, 1.0, 0.75)
		_tajo(b, l, 1.10, 1.12, 0.74, 0.70, 0.0, 0.42, 1.0)
	# la corona de miel
	for q in [[0.80, Vector2(0.34, 1.05), 1.05, 13.0, 0.0], [0.66, Vector2(0.16, 0.58), 1.55, 8.0, 0.03]]:
		_malla(b, _corona(), _mat(S_MIEL, {"modo": 1, "vida": q[0], "corre": (q[1] as Vector2) * es, "alto": float(q[2]) * es * 0.78, "dedos": q[3], "semilla": _azar.randf() * 9.0}), q[0], q[4], p, 1)
	_miel(b, p + Vector3.UP * 0.15, 30, 0.0, Vector2(1.0, 4.2), Vector2(2.4, 5.8), Vector2(0.045, 0.105) * es, 2.2)
	_miel(b, p + Vector3.UP * 0.10, 14, 0.05, Vector2(2.2, 5.0), Vector2(1.0, 3.0), Vector2(0.030, 0.060) * es, 1.9)
	# el suelo
	_zuelo(b, 2, 3.0, 2.6, 0.0, p, {"tarda": 0.50, "corre": Vector2(0.05, 1.08), "giro": _azar.randf() * TAU})
	_suelo(b, 3, 1.45, 4.2, 0.06, p, {"giro": _azar.randf() * TAU, "tinta": CHARCO})
	for i in 5:
		var an := i * TAU / 5.0 + _azar.randf() * 0.8
		_suelo(b, 3, _azar.randf_range(0.30, 0.52), 3.4, 0.45 + 0.08 * _azar.randf(), _piso(p + Vector3(sin(an), 0, cos(an)) * _azar.randf_range(1.5, 2.4)), {"giro": _azar.randf() * TAU, "tinta": CHARCO})
	_suelo(b, 1, 3.3, 0.62, 0.0, p, {"corre": Vector2(0.3, 3.1), "tarda": 0.46, "ancho": 0.80, "color": MIEL, "claro": CREMA, "fuerza": 0.9})
	_onda(b, 0, p, 0.0, 0.66, Vector2(0.4, 3.0), Vector2(0.75, 0.16), Color(0.92, 0.70, 0.40), Color(1.0, 0.95, 0.80))
	_part(b, HUMO, 20, 0.95, 0.0, {"en": p + Vector3.UP * 0.08, "aro": 0.40, "vel": Vector2(1.8, 4.2), "sube": Vector2(0.2, 1.4), "tam": Vector2(0.34, 0.60), "crece": Vector2(0.45, 1.5), "color": Color(0.93, 0.80, 0.60, 0.72), "sortea": 2.0, "gira": 0.2, "tapa": 0.95, "capa": 2})
	_part(b, DESTELLO, 1, 0.36, 0.0, {"en": a, "tam": Vector2(3.8, 3.8), "crece": Vector2(0.4, 1.1), "color": Color(1.0, 0.92, 0.66), "aparece": Vector2(0.04, 0.2), "tapa": 0.2})
	_part(b, CHISPA, 34, 0.70, 0.0, {"en": a, "aro": 0.10, "vel": Vector2(2.0, 6.4), "sube": Vector2(0.8, 6.0), "tam": Vector2(0.09, 0.18), "larga": 3.0, "colores": DORADOS, "gravedad": 9.0, "arrastre": 1.4, "tapa": 0.1})
	_part(b, SUAVE, 24, 1.6, 0.20, {"en": p + Vector3.UP * 0.1, "ancho": 2.6, "hondo": 2.6, "dir": Vector3.UP, "abre": 0.25, "vel": Vector2(0.4, 1.4), "tam": Vector2(0.035, 0.075), "colores": DORADOS, "retardo": 1.0, "ladeo": 0.25, "titila": 0.4, "arrastre": 0.4, "tapa": 0.0})
	_luz(b, 0.70, 0.0, a + Vector3.UP * 0.5, Color(1.0, 0.72, 0.30), 6.0, 7.0)
	_luz(b, 1.8, 0.3, p + Vector3.UP * 0.5, MIEL, 1.4, 3.6, 0.3)
	_llega(b, 0.0, &"furia", a, 99, &"tajo_cruz", 0.9)
	_fin(b)


# ------------------------------------------------------------------ la rabia que sube
## Le pegaron: le vuela pelo, le late la vena, y la miel sube un poco más por la franja.
func _rabia() -> void:
	var b := _nace()
	var es := _e()
	var p: Vector3 = mago.global_transform * Vector3(0, 0.66, 0.84)
	_part(b, DESTELLO, 1, 0.20, 0.0, {"en": p, "tam": Vector2(1.05, 1.05) * es, "crece": Vector2(0.6, 1.1), "color": Color(1.0, 0.97, 0.90), "aparece": Vector2(0.05, 0.15), "tapa": 0.3})
	_part(b, ARO, 1, 0.26, 0.0, {"en": p, "tam": Vector2(0.95, 0.95) * es, "crece": Vector2(0.2, 1.0), "color": Color(1.0, 0.96, 0.90), "tapa": 0.6})
	_part(b, MECHON, 9, 0.85, 0.0, {"en": p, "aro": 0.08, "vel": Vector2(0.5, 1.6), "sube": Vector2(0.8, 2.4), "tam": Vector2(0.07, 0.12) * es, "colores": PELOS, "gira": 1.2, "gravedad": 2.6, "arrastre": 2.0, "ladeo": 0.16, "tapa": 1.0})
	_part(b, ESTRELLA, 4, 0.55, 0.0, {"en": p, "aro": 0.06, "vel": Vector2(0.8, 1.8), "sube": Vector2(0.8, 2.0), "tam": Vector2(0.09, 0.14) * es, "colores": DORADOS, "gira": 1.0, "gravedad": 3.0, "tapa": 1.0})
	_vena(b, 0.10)
	_corre_miel(b, 0.06, 0.45)
	_fin(b)


## Un golpe de luz que corre de la cola hasta donde va llena la franja.
func _corre_miel(b: Dictionary, delay: float, dura: float) -> void:
	var es := _e()
	var hasta: float = clampf(mago.furia, 0.12, 1.0)
	var bo := _part(b, SUAVE, 1, dura + 0.15, delay, {"tam": Vector2(0.46, 0.46) * es, "color": AMBAR, "aparece": Vector2(0.05, 0.8), "tapa": 0.0})
	b.hace.append([delay, delay + dura + 0.15, func(t: float) -> void: bo.global_position = _en(_lomo(), hasta * smoothstep(0.0, dura, t))])
	_part(b, SUAVE, 18, 0.50, delay, {"lista": _hasta(_lomo(), hasta), "orden": 1.0, "retardo": dura, "riega": 0.05 * es, "vel": Vector2(0.0, 0.3), "sube": Vector2(0.4, 1.3), "tam": Vector2(0.05, 0.10) * es, "colores": DORADOS, "titila": 0.3, "tapa": 0.1})


func _se_llena() -> void:                                      # ¡llena! la franja entera se prende y salpica
	var b := _nace()
	var es := _e()
	var pi := _piso(mago.global_position)
	var l := _lomo()
	_part(b, SUAVE, 12, 0.45, 0.0, {"lista": l, "orden": 1.0, "retardo": 0.12, "tam": Vector2(0.42, 0.60) * es, "crece": Vector2(0.4, 1.2), "color": AMBAR, "aparece": Vector2(0.1, 0.3), "tapa": 0.0})
	_part(b, DESTELLO, 7, 0.55, 0.05, {"lista": l, "riega": 0.12 * es, "tam": Vector2(0.28, 0.50) * es, "color": CREMA, "retardo": 0.30, "tapa": 0.2})
	for i in 3: _miel(b, l[2 + i * 2], 5, 0.03 * i, Vector2(0.5, 1.6), Vector2(1.6, 3.2), Vector2(0.026, 0.052) * es, 1.3)
	_part(b, HUMO, 9, 0.9, 0.05, {"lista": l, "riega": 0.05, "vel": Vector2(0.1, 0.4), "sube": Vector2(0.6, 1.5), "tam": Vector2(0.18, 0.30) * es, "crece": Vector2(0.5, 1.6), "color": Color(1.0, 0.90, 0.70, 0.50), "sortea": 2.0, "tapa": 0.7})
	_zuelo(b, 2, 1.45 * es, 1.5, 0.0, pi, {"tarda": 0.45, "corre": Vector2(0.05, 1.05), "giro": _azar.randf() * TAU})
	_suelo(b, 1, 1.6 * es, 0.5, 0.0, pi, {"corre": Vector2(0.3, 1.45) * es, "tarda": 0.38, "ancho": 0.28, "color": MIEL, "claro": CREMA})
	_luz(b, 0.6, 0.0, l[4] + Vector3.UP * 0.5, AMBAR, 3.4, 4.2)
	_fin(b)


func _hervor() -> void:                                        # mientras está llena: salta una gota, sale un vaporcito
	if _vivos.size() > 12: return
	var b := _nace()
	var es := _e()
	var p := _en(_lomo(), _azar.randf_range(0.15, 0.95))
	_miel(b, p, 2, 0.0, Vector2(0.2, 0.7), Vector2(0.9, 1.7), Vector2(0.018, 0.032) * es, 0.8)
	_part(b, HUMO, 2, 0.75, 0.0, {"en": p, "dir": Vector3.UP, "abre": 0.3, "vel": Vector2(0.4, 0.8), "tam": Vector2(0.11, 0.18) * es, "crece": Vector2(0.4, 1.6), "color": Color(1.0, 0.90, 0.72, 0.42), "sortea": 2.0, "tapa": 0.6})
	_part(b, SUAVE, 3, 0.8, 0.0, {"en": p, "aro": 0.05, "sube": Vector2(0.3, 0.8), "tam": Vector2(0.04, 0.07) * es, "colores": DORADOS, "ladeo": 0.1, "titila": 0.3, "tapa": 0.0})
	_fin(b)


# ------------------------------------------------------------------ SIESTA: la burbuja de moco, y revienta
func _burbuja() -> void:
	var b := _nace()
	b["burbuja"] = true
	var es := _e()
	var dura := 1.87
	var m := _mat(S_BURBUJA, {})
	var n := _malla(b, _bola(), m, dura, 0.0, Vector3.ZERO, 6)
	b.hace.append([0.0, dura, func(t: float) -> void:
		if mago.clip() != &"siesta": n.scale = Vector3.ZERO
		else:
			var r: float = 0.5 - 0.5 * cos(t * TAU / 1.05)
			var k := (0.040 + 0.105 * r) * smoothstep(0.0, 0.35, t) + 0.05 * smoothstep(1.35, dura, t)
			var d := (_frente() * 0.8 - _lado() * 0.42 + Vector3.UP * 0.30).normalized()
			n.global_transform = Transform3D(Basis.from_scale(Vector3(1.0, 1.0 + 0.10 * r, 1.0) * k * es), mago.hueso("Nariz", Vector3(-0.022, -0.012, 0.012)) + d * k * es)
			m.set_shader_parameter("tensa", smoothstep(1.4, dura, t))])
	_part(b, ZETA, 5, 1.35, 0.25, {"en": _cabeza(Vector3(-0.05, 0.22, 0.30)), "dir": Vector3(0.25, 1.0, 0.0), "abre": 0.14, "vel": Vector2(0.45, 0.62), "tam": Vector2(0.10, 0.17) * es, "color": Color(1.0, 0.97, 0.90), "retardo": 1.3, "orden": 1.0, "crece": Vector2(0.35, 1.25), "ladeo": 0.10, "arrastre": 0.4, "aparece": Vector2(0.15, 0.55), "tapa": 1.0})
	_fin(b)


func _despierta() -> void:                                     # ¡pop!
	for q in _vivos:
		if q.has("burbuja"): q.life = q.age
	var b := _nace()
	var es := _e()
	var p := _nariz() + _frente() * 0.12 * es
	_part(b, ARO, 1, 0.22, 0.0, {"en": p, "tam": Vector2(0.62, 0.62) * es, "crece": Vector2(0.4, 1.0), "color": Color(0.80, 1.0, 0.92), "aparece": Vector2(0.02, 0.2), "tapa": 0.7})
	_part(b, GOTA, 11, 0.45, 0.0, {"en": p, "aro": 0.12 * es, "vel": Vector2(0.8, 1.9), "sube": Vector2(-0.2, 1.5), "tam": Vector2(0.04, 0.075) * es, "color": Color(0.76, 0.98, 0.88), "gravedad": 7.0, "larga": 1.4, "tapa": 1.0})
	_rayitos(b, 0.06)
	_fin(b)


# ------------------------------------------------------------------ MIEL: su momento favorito
func _gotea() -> void:
	var b := _nace()
	var es := _e()
	var p: Vector3 = _boca() + Vector3.DOWN * 0.05 * es
	_miel(b, p, 3, 0.0, Vector2(0.05, 0.25), Vector2(-0.1, 0.2), Vector2(0.020, 0.034) * es, 1.3)
	_miel(b, p, 2, 0.22, Vector2(0.05, 0.25), Vector2(-0.1, 0.2), Vector2(0.018, 0.030) * es, 1.2)
	_part(b, SUAVE, 9, 0.9, 0.0, {"en": p, "aro": 0.20 * es, "vel": Vector2(0.05, 0.3), "sube": Vector2(0.2, 0.7), "tam": Vector2(0.04, 0.08) * es, "colores": DORADOS, "retardo": 0.4, "ladeo": 0.1, "tapa": 0.1})
	_fin(b)


# ------------------------------------------------------------------ lo de todos los días
func _cachetada() -> void:                                     # se da una cachetada solo y se le pasa
	var b := _nace()
	var es := _e()
	var p := _cabeza(Vector3(0.22, 0.02, 0.26))
	_part(b, DESTELLO, 1, 0.20, 0.0, {"en": p, "tam": Vector2(0.95, 0.95) * es, "crece": Vector2(0.6, 1.1), "color": CREMA, "aparece": Vector2(0.05, 0.2), "tapa": 0.3})
	_part(b, ESTRELLA, 7, 0.65, 0.0, {"en": p, "aro": 0.05, "vel": Vector2(0.8, 1.9), "sube": Vector2(0.6, 2.0), "tam": Vector2(0.09, 0.14) * es, "colores": DORADOS, "gira": 1.2, "gravedad": 3.4, "tapa": 1.0})
	_part(b, ARO, 1, 0.24, 0.0, {"en": p, "tam": Vector2(0.85, 0.85) * es, "crece": Vector2(0.2, 1.0), "color": Color(1.0, 0.95, 0.85), "tapa": 0.6})
	_fin(b)


func _triunfo() -> void:
	var b := _nace()
	var es := _e()
	var p := _cabeza(Vector3(0, 0.36, 0.05))
	for q in [[ESTRELLA, 14, 0.10, 0.18], [GOTA, 12, 0.07, 0.12]]:
		_part(b, q[0], q[1], 1.3, 0.0, {"en": p, "aro": 0.12 * es, "vel": Vector2(0.6, 2.0) * es, "sube": Vector2(1.5, 3.6), "tam": Vector2(q[2], q[3]) * es, "colores": DORADOS, "gravedad": 3.8, "arrastre": 1.7, "gira": 1.4, "ladeo": 0.16, "aparece": Vector2(0.03, 0.72), "tapa": 1.0})
	_part(b, DESTELLO, 7, 0.6, 0.0, {"en": p, "aro": 0.40 * es, "alto": 0.4 * es, "tam": Vector2(0.24, 0.44) * es, "color": CREMA, "retardo": 0.7, "tapa": 0.2})
	_fin(b)


func _alegria() -> void:
	var b := _nace()
	var es := _e()
	var p := _cabeza()
	_part(b, ESTRELLA, 9, 0.85, 0.0, {"en": p, "aro": 0.35 * es, "vel": Vector2(0.4, 1.1), "sube": Vector2(0.8, 1.9), "tam": Vector2(0.08, 0.14) * es, "colores": DORADOS, "retardo": 0.9, "gira": 1.0, "gravedad": 1.8, "tapa": 1.0})
	_part(b, SUAVE, 10, 1.0, 0.0, {"en": p, "aro": 0.40 * es, "sube": Vector2(0.3, 0.9), "tam": Vector2(0.05, 0.10) * es, "colores": DORADOS, "retardo": 0.9, "ladeo": 0.15, "tapa": 0.1})
	_fin(b)


func _pena() -> void:                                          # una lágrima, y otra
	var b := _nace()
	var es := _e()
	for s in [1.0, -1.0]:
		var n := _part(b, GOTA, 1, 0.95, 0.10 if s > 0.0 else 0.55, {"tam": Vector2(0.11, 0.11) * es, "color": Color(0.66, 0.88, 1.0), "crece": Vector2(0.4, 1.0), "aparece": Vector2(0.15, 0.85), "tapa": 1.0})
		b.hace.append([0.10 if s > 0.0 else 0.55, 1.05 if s > 0.0 else 1.50, func(t: float) -> void:
			var u := smoothstep(0.10, 0.55, t)
			n.global_position = _cabeza(Vector3(s * 0.185, 0.06 - 0.10 * u, 0.36)) + Vector3.DOWN * 2.6 * maxf(0.0, t - 0.55) * maxf(0.0, t - 0.55) + _frente() * 0.03])
	_fin(b)


func _carinio() -> void:
	var b := _nace()
	var es := _e()
	_part(b, CORAZON, 6, 1.10, 0.0, {"en": _cabeza(Vector3(0, 0.32, 0.20)), "ancho": 0.55 * es, "hondo": 0.2 * es, "dir": Vector3.UP, "abre": 0.35, "vel": Vector2(0.45, 0.85), "tam": Vector2(0.11, 0.19) * es, "colores": [Color(1.0, 0.36, 0.42), Color(1.0, 0.54, 0.36), Color(1.0, 0.66, 0.24)], "retardo": 0.75, "ladeo": 0.10, "gira": 0.06, "crece": Vector2(0.35, 1.05), "aparece": Vector2(0.12, 0.6), "arrastre": 0.8, "tapa": 0.95})
	_fin(b)


func _sorpresa() -> void:
	var b := _nace()
	_rayitos(b, 0.0)
	_fin(b)


func _rayitos(b: Dictionary, delay: float) -> void:
	var es := _e()
	for i in 7:
		var a := (i - 3) * 0.40
		var d := (_lado() * sin(a) + Vector3.UP * cos(a)).normalized()
		_part(b, CHISPA, 1, 0.36, delay, {"en": _cabeza(Vector3(0, 0.16, 0.15)) + d * 0.46 * es, "dir": d, "abre": 0.0, "vel": Vector2(1.2, 1.3) * es, "tam": Vector2(0.18, 0.18) * es, "color": CREMA if i % 2 == 0 else AMBAR, "larga": 1.6, "arrastre": 5.0, "aparece": Vector2(0.1, 0.35), "tapa": 0.8})


func _susto_bufanda() -> void:                                 # a él nada: a ella le corren gotas de sudor
	var b := _nace()
	var es := _e()
	var p := func() -> Vector3: return mago.hueso("Cobra_Cabeza", Vector3(0, 0.05, 0))
	for i in 3:
		for s in [-1.0, 1.0]:
			_sigue(b, _part(b, GOTA, 2, 0.50, 0.42 * i, {"dir": _lado() * s + Vector3.UP * 1.1, "abre": 0.35, "vel": Vector2(0.8, 1.4) * es, "tam": Vector2(0.05, 0.08) * es, "color": Color(0.70, 0.92, 1.0), "gravedad": 4.0, "arrastre": 1.2, "retardo": 0.10, "larga": 1.2, "aparece": Vector2(0.1, 0.6), "tapa": 1.0}), p)
	_fin(b)


func _suenio() -> void:
	var b := _nace()
	var es := _e()
	_part(b, ZETA, 3, 1.50, 0.0, {"en": _cabeza(Vector3(-0.06, 0.30, 0.22)), "dir": Vector3(0.30, 1.0, 0.05), "abre": 0.10, "vel": Vector2(0.42, 0.52), "tam": Vector2(0.10, 0.17) * es, "color": Color(1.0, 0.97, 0.90), "retardo": 0.9, "orden": 1.0, "crece": Vector2(0.35, 1.25), "ladeo": 0.10, "arrastre": 0.4, "aparece": Vector2(0.15, 0.5), "tapa": 1.0})
	_fin(b)


func _recoge() -> void:
	var b := _nace()
	var es := _e()
	var p: Vector3 = mago.hueso("Garras_R")
	_part(b, TAJO, 1, 0.24, 0.0, {"en": p, "tam": Vector2(0.42, 0.42) * es, "crece": Vector2(0.7, 1.1), "color": CREMA, "tapa": 0.6})
	var q := _part(b, SUAVE, 12, 0.40, 0.02, {"en": p, "aro": 0.30 * es, "vel": Vector2(-0.2, 0.2), "sube": Vector2(0.3, 0.9), "tam": Vector2(0.06, 0.12) * es, "colores": DORADOS, "iman": 1.0, "remolino": 0.4, "retardo": 0.08, "aparece": Vector2(0.1, 0.85), "tapa": 0.2})
	b.hace.append([0.0, 0.5, func(_t: float) -> void: (q.material_override as ShaderMaterial).set_shader_parameter("centro", mago.hueso("Garras_R"))])
	_fin(b)


func _aterriza() -> void:
	var b := _nace()
	var es := _e()
	var p := _piso(mago.global_position)
	_part(b, HUMO, 12, 0.55, 0.0, {"en": p + Vector3.UP * 0.05, "aro": 0.40 * es, "vel": Vector2(1.2, 2.4) * es, "sube": Vector2(0.1, 0.5), "tam": Vector2(0.20, 0.34) * es, "crece": Vector2(0.5, 1.4), "color": Color(POLVO, 0.78), "sortea": 2.0, "tapa": 0.95})
	_onda(b, 0, p, 0.0, 0.38, Vector2(0.35, 1.10) * es, Vector2(0.26, 0.06) * es, POLVO, Color(1, 0.99, 0.94))
	_terrones(b, p + Vector3.UP * 0.03, 5, 0.0, Vector2(0.6, 1.6), Vector2(0.9, 2.0), Vector2(0.03, 0.06), 0.7)
	_fin(b)


func _polvareda() -> void:                                     # se desploma
	var b := _nace()
	var es := _e()
	var p := _piso(mago.global_position)
	_part(b, HUMO, 20, 0.80, 0.0, {"en": p + Vector3.UP * 0.06, "aro": 0.55 * es, "vel": Vector2(1.2, 2.8) * es, "sube": Vector2(0.1, 0.8), "tam": Vector2(0.26, 0.46) * es, "crece": Vector2(0.5, 1.5), "color": Color(POLVO, 0.85), "sortea": 2.0, "tapa": 0.95})
	_onda(b, 0, p, 0.0, 0.48, Vector2(0.5, 1.6) * es, Vector2(0.36, 0.08) * es, POLVO, Color(1, 0.99, 0.94))
	_terrones(b, p + Vector3.UP * 0.04, 8, 0.0, Vector2(0.8, 2.2), Vector2(1.0, 2.6), Vector2(0.04, 0.09), 0.9)
	_part(b, MECHON, 7, 0.95, 0.0, {"en": p + Vector3.UP * 0.25 * es, "aro": 0.35 * es, "vel": Vector2(0.4, 1.3), "sube": Vector2(0.8, 1.9), "tam": Vector2(0.07, 0.12) * es, "colores": PELOS, "gira": 1.2, "gravedad": 2.2, "ladeo": 0.16, "tapa": 1.0})
	_fin(b)


# ------------------------------------------------------------------ las piezas suyas
## En el instante del golpe: suena ahí y le avisa a él.
func _llega(b: Dictionary, delay: float, ataque: StringName, donde: Vector3, parte: int, sonido: StringName, volumen: float) -> void:
	var quien := _a_quien()
	b.avisos.append([delay, func() -> void:
		if sonido != &"": mago.suena(sonido, volumen, donde)
		mago.avisa(ataque, donde, quien[0], parte), false])


## Las cuatro garras en el aire, pegadas a él. lado: 1 = la derecha (barre hacia su izquierda). inclina: cuánto baja en diagonal. En medidas de él.
func _tajo(b: Dictionary, lado: float, inclina: float, radio: float, ancho: float, alto: float, delay: float, vida: float, calor := -1.0) -> void:
	var m := _mat(S_GARRA, {"modo": 0, "vida": vida, "ruido": T_RUIDO, "semilla": _azar.randf() * 9.0, "calor": _calor() if calor < 0.0 else calor})
	var n := _malla(b, _arco(), m, vida, delay, Vector3.ZERO, 8)
	_pegado(b, n, Transform3D(Basis(Vector3.BACK, lado * inclina) * Basis.from_scale(Vector3(lado * radio, ancho, radio)), Vector3(0, alto, 0.02)), delay, vida)


func _pegado(b: Dictionary, n: Node3D, local: Transform3D, delay: float, dur: float) -> void:
	b.hace.append([delay, delay + dur, func(_t: float) -> void: n.global_transform = mago.global_transform * local])


## La marca que queda en el enemigo. en: un lugar o una función que lo da. rodar: hacia dónde va el corte (0 = horizontal, de izquierda a derecha de la pantalla).
func _marca(b: Dictionary, en: Variant, rodar: float, tam: float, delay: float, vida: float, cuantas := 3.0, calor := -1.0, adelante := 0.42) -> void:
	var m := _mat(S_GARRA, {"modo": 1, "vida": vida, "ruido": T_RUIDO, "semilla": _azar.randf() * 9.0, "calor": _calor() if calor < 0.0 else calor, "rodar": rodar, "cuantas": cuantas, "adelante": adelante})
	var n := _malla(b, _cuadro(), m, vida, delay, en if en is Vector3 else Vector3.ZERO, 9)
	n.scale = Vector3.ONE * tam
	if en is Callable: b.hace.append([delay, delay + vida, func(_t: float) -> void: n.global_position = (en as Callable).call()])


## El impacto: destello, aro, chispas hacia donde iba la mano, y miel si está enojado.
func _golpazo(b: Dictionary, a: Vector3, delay: float, gr: float, hacia: Vector3) -> void:
	_part(b, DESTELLO, 1, 0.20 + 0.06 * gr, delay, {"en": a, "tam": Vector2(1.35, 1.35) * gr, "crece": Vector2(0.5, 1.1), "color": Color(1.0, 0.95, 0.80), "aparece": Vector2(0.04, 0.2), "tapa": 0.25})
	_part(b, ARO, 1, 0.26, delay, {"en": a, "tam": Vector2(1.15, 1.15) * gr, "crece": Vector2(0.18, 1.0), "color": AMBAR, "aparece": Vector2(0.02, 0.2), "tapa": 0.45})
	_part(b, CHISPA, roundi(14 * gr), 0.42, delay, {"en": a, "dir": hacia, "abre": 0.70, "vel": Vector2(1.8, 5.6) * sqrt(gr), "tam": Vector2(0.07, 0.13), "larga": 3.0, "colores": DORADOS, "gravedad": 6.0, "arrastre": 2.0, "tapa": 0.2})
	_part(b, HUMO, roundi(5 * gr), 0.40, delay, {"en": a, "aro": 0.08, "vel": Vector2(0.6, 1.5), "sube": Vector2(-0.2, 0.8), "tam": Vector2(0.18, 0.30) * gr, "crece": Vector2(0.4, 1.4), "color": Color(1.0, 0.95, 0.86, 0.60), "sortea": 2.0, "tapa": 0.9})
	if _calor() > 0.34: _miel(b, a, roundi(5 * gr * _calor()) + 1, delay, Vector2(0.8, 2.6), Vector2(0.8, 2.8), Vector2(0.030, 0.058), 1.0)
	_luz(b, 0.24, delay, a, AMBAR, 2.0 * gr, 3.2)


## Goterones de miel de verdad: vuelan, se estiran y quedan aplastados en el suelo.
func _miel(b: Dictionary, en: Vector3, n: int, delay: float, sale: Vector2, sube: Vector2, tam: Vector2, vida: float) -> void:
	var tr: Array[Transform3D] = []
	var cu: Array[Color] = []
	for i in _n(n):
		var a := i * 2.39996 + _azar.randf_range(-0.5, 0.5)
		var v := Vector3(sin(a), 0, cos(a)) * _azar.randf_range(sale.x, sale.y) + Vector3.UP * _azar.randf_range(sube.x, sube.y)
		tr.append(Transform3D(Basis.from_scale(Vector3.ONE * _azar.randf_range(tam.x, tam.y)), v.normalized() * 0.04))
		cu.append(Color(v.x, v.y, v.z, _azar.randf()))
	_muchas(b, _bolita(), tr, cu, [], _mat(S_MIEL, {"modo": 0, "vida": vida, "piso": _piso(en).y + 0.02}), vida, delay, 2).position = en


## Terrones que saltan y rebotan. Con hacia, salen para ese lado; si no, para todos.
func _terrones(b: Dictionary, en: Vector3, n: int, delay: float, sale: Vector2, sube: Vector2, tam: Vector2, vida: float, hacia := Vector3.ZERO, abre := 0.35) -> void:
	for j in 3:
		var tr: Array[Transform3D] = []
		var cu: Array[Color] = []
		var co: Array[Color] = []
		for i in maxi(1, roundi(_n(n) / 3.0)):
			var a := _azar.randf() * TAU
			var v := Vector3(sin(a), 0, cos(a)) * _azar.randf_range(sale.x, sale.y) + Vector3.UP * _azar.randf_range(sube.x, sube.y)
			if hacia != Vector3.ZERO: v = (hacia + Vector3(_azar.randf_range(-1, 1), _azar.randf_range(-1, 1), _azar.randf_range(-1, 1)) * abre).normalized() * _azar.randf_range(sale.x, sale.y)
			tr.append(Transform3D(Basis.from_euler(Vector3(_azar.randf(), _azar.randf(), _azar.randf()) * TAU).scaled(Vector3.ONE * _azar.randf_range(tam.x, tam.y)), v * 0.03))
			cu.append(Color(v.x, v.y, v.z, _azar.randf()))
			co.append(HOJAS[_azar.randi() % 3].darkened(0.12) if _azar.randf() < 0.16 else BARRO[_azar.randi() % 4].lightened(0.08))
		_muchas(b, _mia("Terron_%d" % (j + 1)), tr, cu, co, _mat(S_PIEDRA, {"modo": 0, "vida": vida, "gravedad": 10.5, "piso": _piso(en).y + 0.03}), vida, delay, 1).position = en


func _polvo(b: Dictionary, p: Vector3, n: int, delay: float, gr: float) -> void:
	_part(b, HUMO, n, 0.55, delay, {"en": p + Vector3.UP * 0.05, "aro": 0.30 * gr, "vel": Vector2(1.0, 2.4) * gr, "sube": Vector2(0.1, 0.6), "tam": Vector2(0.20, 0.34) * gr, "crece": Vector2(0.5, 1.4), "color": Color(POLVO, 0.75), "sortea": 2.0, "tapa": 0.95})


func _onda(b: Dictionary, dibujo: int, en: Vector3, delay: float, vida: float, corre: Vector2, alto: Vector2, color: Color, claro: Color) -> void:
	if calidad > 2: return
	_malla(b, _pared(), _mat(S_ONDA, {"dibujo": dibujo, "vida": vida, "tarda": vida * 0.86, "corre": corre, "alto": alto, "color": color, "claro": claro, "ruido": T_RUIDO}), vida, delay, en, 3)


func _zuelo(b: Dictionary, dibujo: int, radio: float, vida: float, delay: float, en: Vector3, p: Dictionary) -> void:
	var q := {"dibujo": dibujo, "radio": radio, "vida": vida, "ruido": T_RUIDO}
	q.merge(p, true)
	_malla(b, _disco_relieve(en, radio) if ground_height.is_valid() and calidad < 3 else _disco(), _mat(S_SUELO_Z, q), vida, delay, en + Vector3(0, 0.024 + 0.003 * dibujo, 0), -8 + dibujo)


## Las mismas llamas de la Brasa, pero de color miel.
func _llamas_miel(b: Dictionary, en: Vector3, radio: float, n: int, delay: float, vida: float, tam: Vector2) -> void:
	n = _n(n)
	var tr: Array[Transform3D] = []
	var cu: Array[Color] = []
	for i in n:
		var a := i * TAU / n + _azar.randf() * 0.3
		var r := radio * _azar.randf_range(0.78, 1.15)
		var p := _piso(en + Vector3(sin(a) * r, 0, cos(a) * r))
		tr.append(Transform3D(Basis.from_scale(Vector3.ONE * _azar.randf_range(tam.x, tam.y)), p - en))
		cu.append(Color(_azar.randf(), _azar.randf() * 0.35, vida * _azar.randf_range(0.65, 1.0), _azar.randf_range(0.62, 0.90)))
	_muchas(b, _cuadro(), tr, cu, [], _mat(S_LLAMA, {"ruido": T_RUIDO, "vida": vida, "claro": Color(1.0, 0.78, 0.26), "medio": Color(1.0, 0.50, 0.06), "hondo": Color(0.86, 0.26, 0.02)}), vida + 0.3, delay, 5).position = en


## La estela por donde pasaron de verdad esas garras.
func _estelas(b: Dictionary, huesos: Array, delay: float, dur: float, ancho: float, memoria := 0.15) -> void:
	for h in huesos:
		var pie := str(h).begins_with("GarrasPie")
		for j in ([-1.5, -0.5, 0.5, 1.5] if calidad < 2 else [0.0]):
			var m := _mat(S_ESTELA, {"ancho": ancho * (1.0 if calidad < 2 else 2.5), "calor": _calor()})
			var n := _malla(b, _cinta(), m, dur + memoria, delay, Vector3.ZERO, 8)
			n.custom_aabb = AABB(Vector3(-4000, -400, -4000), Vector3(8000, 800, 8000))
			var pu: Array = []
			var de := Vector3(j * (0.034 if pie else 0.048), -0.02, 0.06 if pie else 0.13)
			b.hace.append([delay, delay + dur + memoria, func(t: float) -> void:
				if t <= dur: pu.push_front([mago.hueso(h, de), t])
				while pu.size() > 2 and t - float(pu.back()[1]) > memoria: pu.pop_back()
				if pu.is_empty(): return
				var v := PackedVector3Array()
				for i in 12: v.append(pu[mini(i, pu.size() - 1)][0])
				m.set_shader_parameter("p", v)
				m.set_shader_parameter("n", float(clampi(pu.size(), 1, 12)))
				m.set_shader_parameter("fuerza", 0.85 * (1.0 - smoothstep(dur, dur + memoria, t)))])


static func _mia(nombre: String) -> Mesh:
	if not _mallas.has(nombre):
		var n := MIS_FORMAS.instantiate()
		for q in n.find_children("*", "MeshInstance3D", true, false): _mallas[str(q.name)] = (q as MeshInstance3D).mesh
		n.free()
	return _mallas[nombre]


## La banda por donde pasa la mano: de +X, por delante, hasta -X. De radio 1 y de alto 1.
static func _arco() -> Mesh:
	return _rejilla("arco_garra", 28, 4, func(u: float, w: float) -> Array:
		var a := lerpf(1.50, -1.50, u)
		var p := Vector3(sin(a), w - 0.5, cos(a))
		return [Vector3(p.x, p.y, p.z), Vector3(sin(a), 0, cos(a)), Vector2(u, w)])


## El aro del molinete: una falda redonda, más baja adentro que afuera, para que se vea también de costado. UV.y: de adentro hacia afuera.
static func _falda() -> Mesh:
	return _rejilla("falda", 56, 4, func(u: float, w: float) -> Array:
		return [Vector3(sin(u * TAU) * lerpf(0.72, 1.20, w), lerpf(-0.16, 0.16, w), cos(u * TAU) * lerpf(0.72, 1.20, w)), Vector3.UP, Vector2(u, w)])


static func _cono() -> Mesh: return _rejilla("cono", 28, 26, func(u: float, w: float) -> Array: return [Vector3(sin(u * TAU), cos(u * TAU), w), Vector3(sin(u * TAU), cos(u * TAU), 0), Vector2(u, w)])
static func _corona() -> Mesh: return _rejilla("corona", 150, 20, func(u: float, w: float) -> Array: return [Vector3(sin(u * TAU), w, cos(u * TAU)), Vector3(sin(u * TAU), 0, cos(u * TAU)), Vector2(u, w)])
static func _pared() -> Mesh: return _rejilla("pared", 40, 6, func(u: float, w: float) -> Array: return [Vector3(sin(u * TAU), w, cos(u * TAU)), Vector3(sin(u * TAU), 0, cos(u * TAU)), Vector2(u, w)])
static func _bolita() -> Mesh:
	return _rejilla("bolita", 12, 8, func(u: float, w: float) -> Array:
		var p := Vector3(sin(u * TAU) * sin(w * PI), cos(w * PI), cos(u * TAU) * sin(w * PI))
		return [p, p, Vector2(u, w)])
